// 내보내기 파일 이름 시험 (+ 세대 화면 「카드」, 현황 숫자 칸 누르기): 시연 백업 복원 → 엑셀·백업 내보내기를 모두 눌러, 앱이 붙인 파일 이름과 알림을 본다.
// 이름은 「단지_무엇을_날짜.확장자」이고, 무엇을에는 동·세대 수·기준이 들어가야 한다. "bad": []이면 통과
// 브라우저는 UTF-8 로캘로 띄운다(C 로캘이면 한글 파일 이름이 download로 바뀌어 받힌다. 실제 기기와는 상관없음)
// 먼저 python pwa/build_pwa.py, 그리고 src/에서 python -m http.server 8099 --bind 127.0.0.1
const { chromium } = require('playwright'); const fs = require('fs');
const DEMO = __dirname + '/../../demo/out/', URL0 = 'http://localhost:8099/pwa/upload/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch({args: ['--lang=ko-KR'], env: {...process.env, LANG: 'C.UTF-8', LC_ALL: 'C.UTF-8'}}), errs = [], R = {names: {}, bad: []};
  const ctx = await b.newContext({viewport: {width: 1440, height: 900}, locale: 'ko-KR', acceptDownloads: true});
  await ctx.addInitScript(() => { window.showSaveFilePicker = undefined; const ck = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) window.__lastName = this.download; return ck.call(this); }; });
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(e.message));
  const go = async h => { await p.evaluate(x => { location.hash = x; }, h); await sleep(500); };
  const grab = async (key, sel) => {
    await p.evaluate(() => { window.__lastName = ''; });
    const [dl] = await Promise.all([p.waitForEvent('download', {timeout: 60000}), p.click(sel)]);
    const name = await p.evaluate(() => window.__lastName), file = dl.suggestedFilename(); await sleep(300);
    const toast = ((await p.textContent('#toast').catch(() => '')) || '').trim();
    R.names[key] = name;
    if (file !== name) R.bad.push(`${key}: 받은 파일 이름 ${file} ≠ ${name}`);
    if (/\.xlsx$/.test(name) && !toast.includes(name)) R.bad.push(`${key}: 알림에 파일 이름 없음 (${toast})`);
  };
  await p.goto(URL0); await sleep(1200); await go('#manage');
  await p.setInputFiles('#impFile', {name: 'b.json', mimeType: 'application/json', buffer: fs.readFileSync(DEMO + '시연_준비완료_백업.json')}); await sleep(3000);
  await go('#manage');
  await grab('all', '[data-act="x-all"]');
  await grab('elev', '[data-act="x-elev"]');
  await grab('card', '[data-act="x-card"]:not([data-v])');
  await grab('hist', '[data-act="x-hist"]');
  if (await p.$('[data-act="x-work"]')) await grab('work', '[data-act="x-work"]');
  await grab('backup', '[data-act="proj-export"]');
  await go('#overview'); await grab('pivot', '[data-act="x-pivot"]');
  await go('#units'); await p.click('[data-act="uv-mode"][data-v="view"]').catch(() => {}); await sleep(200);
  await p.click('[data-act="uv-dong"][data-v="102"]'); await sleep(300);
  await grab('card102', '[data-act="x-card"][data-v="102"]');
  await go('#compare');
  { const n0 = await p.evaluate(() => ({tag: document.querySelector('.cmp-top .tag').textContent, clr: document.querySelector('[data-act="cmp-clear"]').disabled, badge: (document.getElementById('cmpBadge') || {}).textContent || '', all: document.querySelector('[data-act="cmp-fd-all"]').getAttribute('aria-pressed')}));
    if (!/^0세대/.test(n0.tag) || !n0.clr || /[1-9]/.test(n0.badge) || n0.all !== 'true') R.bad.push('세대 비교 처음 들어갔을 때 고른 세대가 있음 ' + JSON.stringify(n0)); }   // v1.4.17: 처음엔 아무 세대도 안 고르고 동은 전체
  await p.click('[data-act="cmp-fd-all"]'); await sleep(200);
  const keys = await p.$$eval('[data-act="cmp-toggle"]', bs => bs.map(x => x.dataset.key).filter(k => k.startsWith('103-')).slice(0, 3));
  for (const k of keys) { await p.click(`[data-act="cmp-toggle"][data-key="${k}"]`); await sleep(120); }
  await grab('cmp', '[data-act="x-cmp"]');
  await grab('cardSel', '[data-act="x-card-sel"]');
  // 세대 화면의 「카드」(한 세대)
  await go('#units'); await p.click('[data-act="uv-dong"][data-v="101"]'); await sleep(300); await p.click('#cell-101-303'); await sleep(500);
  await grab('cardOne', '[data-act="x-card-one"]');
  // 현황 숫자 칸 → 세대 비교에 담기 (연계 규칙 위반, 옵션계약 미체결)
  R.statGo = {};
  for (const k of ['bad', 'unc', 'paid']) {
    await go('#overview'); const want = await p.$eval(`[data-act="stat-go"][data-v="${k}"] b`, b => b.textContent.trim());
    await p.click(`[data-act="stat-go"][data-v="${k}"]`); await sleep(600);
    const got = await p.evaluate(() => ({hash: location.hash, n: (document.querySelector('.cmp-top .tag') || {}).textContent || ''}));
    R.statGo[k] = [want, got.n];
    if (got.hash !== '#compare' || got.n.replace(/[^0-9]/g, '') !== want.replace(/[^0-9]/g, '')) R.bad.push(`statGo ${k}: 숫자 ${want}, 비교 ${got.n} ${got.hash}`);
  }
  const d = new Date(), st = String(d.getFullYear()).slice(2) + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0');
  const want = {all: /^데모센트럴자이_전체세대목록_536세대_/, elev: /^데모센트럴자이_동별배치도_[^_]+_/, card: /^데모센트럴자이_전체_옵션카드_536세대_/, hist: /^데모센트럴자이_변경이력_\d+건_/,
    work: /^데모센트럴자이_시공현황_/, backup: /^데모센트럴자이_백업_.*\.json$/, pivot: /^데모센트럴자이_집계표_(타입|동|동라인)별_/, card102: /^데모센트럴자이_102동_옵션카드_\d+세대_/,
    cmp: /^데모센트럴자이_103동_세대비교_3세대_/, cardOne: /^데모센트럴자이_101-303_옵션카드_/, cardSel: /^데모센트럴자이_103동_선택3세대_옵션카드_/};
  for (const [k, re] of Object.entries(want)) { const n = R.names[k]; if (n == null) { if (k !== 'work') R.bad.push(`${k}: 받지 못함`); continue; } if (!re.test(n) || !n.includes('_' + st + '.')) R.bad.push(`${k}: 이름 ${n}`); }
  R.errors = errs;
  console.log(JSON.stringify(R, null, 1));
  await b.close();
})();
