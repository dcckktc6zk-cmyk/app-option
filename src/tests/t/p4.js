// 옵션 사진 기능 시험 (설치형 웹앱, 폰 화면)
const { chromium, devices } = require('playwright'); const cp = require('child_process'); const fs = require('fs');
const SRV = require('path').resolve(__dirname, '..', '..'), SH = '../mob/', IM = '../imgs/';
const XL = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
const F = (f, m) => ({name: f.split('/').pop(), mimeType: m, buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const srv = cp.spawn(process.platform === 'win32' ? 'python' : 'python3', ['-m', 'http.server', '8099', '--bind', '127.0.0.1'], {cwd: SRV, stdio: 'ignore'}); await sleep(800);
  const URL0 = 'http://localhost:8099/pwa/upload/', R = {}, errs = [];
  const b = await chromium.launch(); const ctx = await b.newContext({...devices['Pixel 7'], acceptDownloads: true}); const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  await p.goto(URL0 + '#manage'); await sleep(1000);
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx', XL)); await p.waitForSelector('input[name="impMode"]', {timeout: 60000});
  await p.fill('#impName', '테스트 단지 K'); await p.press('#impName', 'Tab'); await p.click('[data-act="imp-commit"]'); await sleep(1500);
  await p.goto(URL0 + '#manage'); await sleep(600);
  const ids = await p.evaluate(() => { const r = {}; document.querySelectorAll('input[data-ch="opt-name"]').forEach(i => { r[i.value] = i.dataset.o; }); return r; });
  const chIds = async (oname) => p.evaluate(o => { const r = {}; document.querySelectorAll(`input[data-ch="ch-name"][data-o="${o}"]`).forEach(i => { r[i.value] = i.dataset.c; }); return r; }, ids[oname]);
  const art = ids['거실 아트월'], artC = await chIds('거실 아트월'), sm = ids['스마트홈'], smC = await chIds('스마트홈');
  R.ids = {art, artC, sm, smC};
  const up = async (o, c, file, mime) => { await p.setInputFiles(`input[data-ch="img-file"][data-o="${o}"][data-c="${c}"]`, F(IM + file, mime)); await sleep(1500); };
  await up(art, artC['대리석'], 'a_marble.jpg', 'image/jpeg');
  await up(art, artC['세라믹 포세린'], 'b_ceramic.jpg', 'image/jpeg');
  await up(art, artC['기본'], 'c_basic.jpg', 'image/jpeg');
  await up(sm, smC['IoT 프리미엄'], 'd_png.png', 'image/png');
  R.store = await p.evaluate(() => new Promise(res => { const r = indexedDB.open('aptopt-img', 1); r.onsuccess = () => { const q = r.result.transaction('img').objectStore('img').getAll(); q.onsuccess = () => res(q.result.map(x => ({w: x.w, h: x.h, kb: Math.round(x.buf.byteLength / 1024), tkb: Math.round(x.tbuf.byteLength / 1024)}))); }; }));
  R.manageThumbs = await p.$$eval('.cthumb img', es => es.map(e => !!e.src && e.naturalWidth > 0).length);
  await p.$eval(`input[data-ch="img-file"][data-o="${art}"]`, e => e.closest('.oedit').scrollIntoView()); await p.screenshot({path: SH + 'img_manage.png'});
  // 세대 화면: 대리석 선택 세대 찾기
  const key = await p.evaluate(() => { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.includes('/chunks/')) { const v = JSON.parse(localStorage.getItem(k)); const u = v.units.find(u => u.c === 1 && u.s && Object.values(u.s).length > 5); if (u) return v.dong + '-' + u.h; } } });
  R.key = key;
  await p.goto(URL0 + '#units'); await sleep(600);
  await p.fill('#gq', key); await p.press('#gq', 'Enter'); await sleep(1200);
  R.unitThumbs = await p.$$eval('.othumb', es => es.map(e => e.textContent.trim() || 'img'));
  await p.$eval('.othumb', e => e.scrollIntoView({block: 'center'})); await sleep(300); await p.screenshot({path: SH + 'img_unit.png'});
  await p.click('.othumb'); await sleep(800);
  R.lb = {cap: await p.textContent('#lb .lb-cap'), n: await p.textContent('#lb .lb-n'), loaded: await p.$eval('#lb .lb-img img', e => e.naturalWidth)};
  await p.screenshot({path: SH + 'img_lightbox.png'});
  await p.click('#lb .lb-f').catch(() => {}); await sleep(500); R.lb.next = await p.textContent('#lb .lb-cap');
  await p.goBack(); await sleep(500); R.lb.closedByBack = !(await p.$('#lb'));
  R.hashAfterBack = await p.evaluate(() => location.hash);
  // 현황 사진첩
  await p.goto(URL0 + '#overview'); await sleep(800);
  R.gallery = await p.$$eval('.gal-c', es => es.map(e => e.innerText.replace(/\s+/g, ' ')));
  await p.$eval('.gal', e => e.scrollIntoView()); await sleep(300); await p.screenshot({path: SH + 'img_gallery.png'});
  // 사진 빼기 → 되돌리기
  await p.goto(URL0 + '#manage'); await sleep(500);
  await p.click(`[data-act="img-del"][data-o="${sm}"]`); await sleep(500);
  R.afterDel = await p.$$eval(`[data-act="img-del"]`, es => es.length);
  await p.keyboard.press('Control+z'); await sleep(700);
  R.afterUndo = await p.$$eval(`[data-act="img-del"]`, es => es.length);
  R.usageLine = ((await p.textContent('main')).match(/옵션 사진 \d+장[^)]*\)/) || [''])[0];
  // 백업 (사진 포함)
  await p.evaluate(() => { window.showSaveFilePicker = undefined; });
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 20000}), p.click('section.panel:has(h2:text("이 기기에 저장")) [data-act="proj-export"]')]);
  const bp = '../big/img_backup.json'; await dl.saveAs(bp); const bj = JSON.parse(fs.readFileSync(bp, 'utf8'));
  R.backup = {images: Object.keys(bj.images || {}).length, kb: Math.round(fs.statSync(bp).size / 1024)};
  // 전체 교체해도 사진 유지
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx', XL)); await p.waitForSelector('input[name="impMode"]', {timeout: 60000});
  await p.check('#impRep'); await sleep(300); await p.click('[data-act="imp-commit"]'); await sleep(1500);
  await p.goto(URL0 + '#manage'); await sleep(600); R.afterReplace = await p.$$eval('.cthumb', es => es.length);
  await ctx.close();
  // 새 폰(빈 저장소)에서 백업 복원 → 사진도 복원
  const c2 = await b.newContext({...devices['Pixel 7']}); const p2 = await c2.newPage(); p2.on('pageerror', e => errs.push('p2 ' + e.message));
  await p2.goto(URL0 + '#manage'); await sleep(900);
  await p2.setInputFiles('#impFile', F(bp, 'application/json')); await sleep(2500);
  R.restore = {toast: await p2.textContent('#toast'), gallery: await p2.$$eval('.gal-c img', es => es.filter(e => e.naturalWidth > 0).length)};
  await c2.close();
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close(); srv.kill();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
