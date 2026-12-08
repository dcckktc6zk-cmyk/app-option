const { chromium } = require('playwright'); const fs = require('fs');
const T = '../t/', U = './';
const PAGE = require('path').resolve('../split/pagem.html');
// 원본 '집계' 시트 (타입별): 시스템에어컨 2·3·4·5대 / 시스클라인 2·3·5·6대 / 전열교환기 / 오브제 / 광파오븐 / 식기세척기
const EXP = {'59': [20,0,0,0, 2,0,0,0, 0,2,2,1], '74': [23,0,0,0, 2,0,0,0, 0,1,9,1], '84A': [413,90,20,0, 40,10,7,0, 21,37,159,115], '84B': [148,26,0,0, 19,3,3,0, 12,17,51,36], '114': [0,144,24,0, 30,1,4,3, 24,29,69,71], '152': [0,0,1,0, 0,0,0,0, 0,0,0,0], '162': [0,0,0,1, 1,0,0,0, 0,0,1,0], '178': [0,0,0,1, 0,0,0,0, 0,0,0,0]};
(async () => {
  const b = await chromium.launch(), errs = [], ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed=' + fs.readFileSync(T + 'seed.json', 'utf8') + ';'); await page.addInitScript({path: T + 'mock.js'});
  await page.goto(require('url').pathToFileURL(PAGE).href + '#manage'); await page.waitForTimeout(500);
  await page.setInputFiles('#impFile', {name: '실제단지 유상옵션 계약현황_260430.xlsx', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: fs.readFileSync(U + 'src.xlsx')});
  await page.waitForSelector('input[name="impMode"]', {timeout: 120000}); await page.waitForTimeout(300);
  if (!(await page.$('#impNew:checked'))) await page.check('#impNew'); await page.click('[data-act="imp-commit"]'); await page.waitForTimeout(900);
  const got = await page.evaluate(() => {
    const {opts, units, sel, chName, baseId} = window.__T(), os = opts(), L = units().list, out = {}, by = n => os.find(o => o.name === n);
    const ac = by('시스템에어컨'), sc = by('시스클라인'), rest = ['전열교환기', '오브제컬렉션', '광파오븐', '식기세척기'].map(by);
    const nOf = (o, u) => { const c = sel(u, o); if (c == null || c === baseId(o)) return 0; const m = chName(o, c).match(/(\d)대/); return m ? +m[1] : -1; };
    L.forEach(u => { const t = u.t || '?', r = out[t] || (out[t] = Array(12).fill(0)); const a = nOf(ac, u), s = nOf(sc, u); if (a) r[[2, 3, 4, 5].indexOf(a)]++; if (s) r[4 + [2, 3, 5, 6].indexOf(s)]++; rest.forEach((o, i) => { const c = sel(u, o); if (c != null && c !== baseId(o)) r[8 + i]++; }); });
    const paid = L.filter(u => os.some(o => { const c = sel(u, o); return c != null && c !== baseId(o); })).length;
    const na = os.map(o => [o.name, L.filter(u => sel(u, o) == null).length]);
    const memo = L.filter(u => u.m && u.m !== '옵션미선택').map(u => u.d + '-' + u.h + ': ' + u.m).slice(0, 12);
    return {byType: out, paid, total: L.length, notApplicable: na, memo};
  });
  const bad = []; for (const t of Object.keys(EXP)) { const g = got.byType[t] || []; EXP[t].forEach((v, i) => { if (g[i] !== v) bad.push(`${t}[${i}] ${g[i]} ≠ ${v}`); }); }
  const tile = (await page.textContent('.stats').catch(() => '')).replace(/\s+/g, ' ').slice(0, 200);
  console.log(JSON.stringify({bad, paid: got.paid, total: got.total, notApplicable: got.notApplicable, memo: got.memo, tile, errs}, null, 1));
  await b.close();
})();
