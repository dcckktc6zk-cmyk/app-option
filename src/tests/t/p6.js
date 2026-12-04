// 연계 규칙 + 층 한 번에 완료 시험
const { chromium, devices } = require('playwright'); const cp = require('child_process'); const fs = require('fs');
const SRV = require('path').resolve(__dirname, '..', '..'), SH = '../mob/';
const F = (f, m) => ({name: f.split('/').pop(), mimeType: m, buffer: fs.readFileSync(f)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const srv = cp.spawn(process.platform === 'win32' ? 'python' : 'python3', ['-m', 'http.server', '8099', '--bind', '127.0.0.1'], {cwd: SRV, stdio: 'ignore'}); await sleep(800);
  const URL0 = 'http://localhost:8099/pwa/upload/', R = {}, errs = [], EXP = JSON.parse(fs.readFileSync('../big/expect.json', 'utf8'));
  const b = await chromium.launch(); const ctx = await b.newContext({...devices['Pixel 7']}); const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const txt = async sel => ((await p.textContent(sel)) || '').replace(/\s+/g, ' ').trim();
  await p.goto(URL0 + '#manage'); await sleep(900);
  await p.setInputFiles('#impFile', F('../big/더미_형별계약내역_테스트단지K_1차.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')); await p.waitForSelector('input[name="impMode"]', {timeout: 60000});
  await p.click('[data-act="imp-commit"]'); await sleep(1500);
  await p.goto(URL0 + '#manage'); await sleep(500);
  const addRule = async (a, ac, bb, bc) => {
    await p.selectOption('#rA', {label: a}); await sleep(200); await p.selectOption('#rAc', {label: ac}); await sleep(200);
    await p.selectOption('#rB', {label: bb}); await sleep(200); await p.locator('[data-act="rule-bc"]', {hasText: new RegExp('^' + bc.replace(/[()+]/g, m => '\\' + m) + '$')}).click(); await sleep(200);
    await p.click('[data-act="rule-add"]'); await sleep(400); return txt('#toast');
  };
  R.r1 = await addRule('시스템 에어컨', '전실(5대)', '발코니 확장', '확장');
  R.r2 = await addRule('쿡탑', '4구 인덕션(전기용량 증설 필요)', '전기용량 증설', '신청(+3kW)');
  await p.$eval('#rA', e => e.closest('section').scrollIntoView()); await p.screenshot({path: SH + 'r_manage.png'});
  await p.goto(URL0 + '#overview'); await sleep(700);
  R.tile = ((await txt('.stats')).match(/(\d+)연계 규칙 위반 세대/) || [])[1];
  const chips = await p.$$eval('.rviol .chip', es => es.map(e => e.textContent));
  R.chips = chips.sort().join(','); R.expected = EXP.v1.viol.map(v => v[0]).sort().join(',');
  await p.$eval('.rviol', e => e.closest('section').scrollIntoView()); await p.screenshot({path: SH + 'r_overview.png'});
  await p.click('.rviol .chip'); await sleep(800);
  R.unitWarn = (await txt('.uv .warnbox').catch(() => '')).slice(0, 120);
  // 층 한 번에 완료
  await p.goto(URL0 + '#units'); await sleep(400); await p.click('[data-act="uv-mode"][data-v="work"]'); await sleep(300);
  await p.click('[data-act="uv-dong"][data-v="101"]'); await sleep(200); await p.selectOption('#uvWork', {label: '시스템 에어컨'}); await sleep(300);
  R.before = await txt('.wsum');
  const fl = await p.$$eval('.flb', es => es.map(e => e.dataset.f)); 
  await p.click(`.flb[data-f="${fl[3]}"]`); await sleep(400);
  R.floorToast = await txt('#toast'); R.after = await txt('.wsum');
  await p.keyboard.press('Control+z'); await sleep(400); R.afterUndo = await txt('.wsum');
  // 규칙 삭제 → 되돌리기
  await p.goto(URL0 + '#manage'); await sleep(400); await p.click('[data-act="rule-del"]'); await sleep(300);
  R.rulesAfterDel = await p.$$eval('.rl', es => es.length); await p.keyboard.press('Control+z'); await sleep(400); R.rulesAfterUndo = await p.$$eval('.rl', es => es.length);
  R.errors = errs; console.log(JSON.stringify(R, null, 1)); await b.close(); srv.kill();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
