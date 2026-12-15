// 세대별 옵션 카드(엑셀) 시험: 빈 앱에 시연 백업을 복원 → 관리 → 「세대별 옵션 카드」와 세대별 화면의 「옵션 카드」(한 동)를 받아
// 세대 비교에서 몇 세대만 담아 「옵션 카드」(sel.xlsx), 한 세대만 담아 받기(파일 이름 확인)도 한다.
// tests/t/out_card/에 저장한다. 내용 검사는 cardcheck.py가 한다 (세대 수·● 개수·이름이 없는지·쪽 나누기)
// 먼저 python pwa/build_pwa.py, 그리고 src/에서 python -m http.server 8099 --bind 127.0.0.1
const { chromium } = require('playwright'); const fs = require('fs');
const D = __dirname + '/', DEMO = D + '../../demo/out/', OUT = D + 'out_card/', URL0 = 'http://localhost:8099/pwa/upload/';
fs.mkdirSync(OUT, {recursive: true});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), errs = [], R = {};
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}, acceptDownloads: true});
  await ctx.addInitScript(() => { window.showSaveFilePicker = undefined; const ck = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) window.__lastName = this.download; return ck.call(this); }; });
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
  // 세대 비교에서 고른 세대만
  await p.evaluate(() => { location.hash = '#compare'; }); await sleep(500);
  await p.click('[data-act="cmp-fd-all"]'); await sleep(200);
  R.cmpStart = (await p.textContent('.cmp-top .tag')).trim();   // v1.4.17: 처음엔 "0세대 선택" (전에는 첫 동이 모두 담겨 있어 비웠음)
  const keys = await p.$$eval('[data-act="cmp-toggle"]', bs => { const k = bs.map(b => b.dataset.key); return [k[0], k[5], k[k.length - 1], k[Math.floor(k.length / 2)]]; });
  for (const k of keys) { await p.click(`[data-act="cmp-toggle"][data-key="${k}"]`); await sleep(120); }
  R.selKeys = keys;
  R.selSize = await download('[data-act="x-card-sel"]', OUT + 'sel.xlsx');
  R.selName = await p.evaluate(() => window.__lastName);
  R.toastSel = ((await p.textContent('#toast').catch(() => '')) || '').trim();
  await p.click('[data-act="cmp-clear"]'); await sleep(200);
  await p.click(`[data-act="cmp-toggle"][data-key="${keys[1]}"]`); await sleep(200);
  { const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click('[data-act="x-card-sel"]')]); R.oneName = await p.evaluate(() => window.__lastName); await dl.saveAs(OUT + 'one.xlsx'); }
  // 관리 → 「옵션 구성으로 가기」 → 선택지 「사진」 버튼이 화면에 보이는지
  await p.evaluate(() => { location.hash = '#manage'; }); await sleep(500);
  await p.click('[data-act="go-optcfg"]'); await sleep(900);
  R.photoBtnVisible = await p.evaluate(() => { const el = document.querySelector('#optCfg label.img-add, #optCfg .cthumb'); if (!el) return false; const r = el.getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight; });
  fs.writeFileSync(OUT + 'sel_keys.json', JSON.stringify({sel: keys, one: [keys[1]]}));
  R.errors = errs;
  console.log(JSON.stringify(R, null, 1));
  await b.close();
})();
