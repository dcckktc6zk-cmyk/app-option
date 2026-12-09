// 세대별 옵션 카드(엑셀) 시험: 빈 앱에 시연 백업을 복원 → 관리 → 「세대별 옵션 카드」와 세대별 화면의 「옵션 카드」(한 동)를 받아
// tests/t/out_card/에 저장한다. 내용 검사는 cardcheck.py가 한다 (세대 수·● 개수·이름이 없는지·쪽 나누기)
// 먼저 python pwa/build_pwa.py, 그리고 src/에서 python -m http.server 8099 --bind 127.0.0.1
const { chromium } = require('playwright'); const fs = require('fs');
const D = __dirname + '/', DEMO = D + '../../demo/out/', OUT = D + 'out_card/', URL0 = 'http://localhost:8099/pwa/upload/';
fs.mkdirSync(OUT, {recursive: true});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), errs = [], R = {};
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}, acceptDownloads: true});
  await ctx.addInitScript(() => { window.showSaveFilePicker = undefined; });
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  const download = async (sel, to) => { const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click(sel)]); await dl.saveAs(to); return fs.statSync(to).size; };
  await p.goto(URL0); await sleep(1200);
  await p.evaluate(() => { location.hash = '#manage'; }); await sleep(500);
  await p.setInputFiles('#impFile', {name: '시연_준비완료_백업.json', mimeType: 'application/json', buffer: fs.readFileSync(DEMO + '시연_준비완료_백업.json')}); await sleep(3000);
  await p.evaluate(() => { location.hash = '#manage'; }); await sleep(500);
  R.allSize = await download('[data-act="x-card"]:not([data-v])', OUT + 'all.xlsx');
  R.toastAll = ((await p.textContent('#toast').catch(() => '')) || '').trim();
  await p.evaluate(() => { location.hash = '#units'; }); await sleep(400);
  await p.click('[data-act="uv-mode"][data-v="view"]').catch(() => {}); await sleep(200);
  await p.click('[data-act="uv-dong"][data-v="102"]'); await sleep(300);
  R.dongSize = await download('[data-act="x-card"][data-v="102"]', OUT + 'd102.xlsx');
  R.errors = errs;
  console.log(JSON.stringify(R, null, 1));
  await b.close();
})();
