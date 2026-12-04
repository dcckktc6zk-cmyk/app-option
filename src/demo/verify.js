// 시연 자료 검증: 1차 두 파일 동시 가져오기 → 세대·옵션 값이 정답과 같은지, 2차 두 파일 → '바뀐 내용만 반영' 목록이 정답과 같은지
const { chromium } = require('playwright'); const fs = require('fs');
const SP = require('path').resolve(__dirname, '..', 'tests') + '/', D = __dirname + '/', T = SP + 't/';   // 시험 도구(mock.js, pagem.html)는 tests 폴더
const PAGE = SP + 'split/pagem.html', E = JSON.parse(fs.readFileSync(D + 'expect.json', 'utf8'));
const X = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', f = n => ({name: n, mimeType: X, buffer: fs.readFileSync(D + 'out/' + n)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(), errs = [], ctx = await b.newContext({viewport: {width: 1440, height: 900}}); await ctx.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  await page.addInitScript('window.__seed={}; window.__maskDefault=true;'); await page.addInitScript({path: T + 'mock.js'});
  await page.goto(require('url').pathToFileURL(PAGE).href + '#manage'); await sleep(600);
  const R = {};
  const txt = async sel => ((await page.textContent(sel).catch(() => '')) || '').replace(/\s+/g, ' ').trim();
  // ── 1차 ──
  let t0 = Date.now();
  await page.setInputFiles('#impFile', [f(E.files['1a']), f(E.files['1b'])]);
  await page.waitForSelector('input[name="impMode"]', {timeout: 120000}); R.t_read1 = Date.now() - t0; await sleep(300);
  R.imp1 = (await txt('.mg section.panel')).slice(0, 900);
  R.pname = await page.$eval('#impName', e => e.value).catch(() => null);
  R.maskChecked = await page.$eval('#impMask', e => e.checked).catch(() => null);
  if (!(await page.$('#impNew:checked'))) await page.check('#impNew');
  await page.click('[data-act="imp-commit"]'); await sleep(1200);
  const dump = () => page.evaluate(() => {
    const {opts, units, sel, chName, meta} = window.__T(), os = opts(), out = {}, fl = meta().flags || [];
    units().list.forEach(u => { const s = {}; os.forEach(o => { const c = sel(u, o); s[o.name] = c == null ? null : chName(o, c); }); const fx = fl.find(x => x.id === u.f); out[u.d + '-' + u.h] = {t: u.t || '', c: u.c, f: fx ? fx.color : '', n: u.n || '', s, m: u.m || ''}; });
    return {opts: os.map(o => [o.name, o.choices.map(c => c.name)]), units: out, flags: fl, name: meta().name};
  });
  const A = await dump(); R.opts1 = A.opts; R.flags1 = A.flags; R.name1 = A.name;
  const bad1 = []; let n1 = 0;
  for (const [k, e] of Object.entries(E.dump1)) {
    const g = A.units[k]; if (!g) { bad1.push([k, 'missing']); continue; } n1++;
    if (g.t !== e.t) bad1.push([k, 't', g.t, e.t]); if (g.c !== e.c) bad1.push([k, 'c', g.c, e.c]);
    if ((g.f || '').toUpperCase() !== (e.f || '').toUpperCase()) bad1.push([k, 'f', g.f, e.f]);
    for (const [o, v] of Object.entries(e.s)) if ((g.s[o] ?? null) !== v) bad1.push([k, o, g.s[o], v]);
    for (const o of Object.keys(g.s)) if (!(o in e.s) && g.s[o] != null) bad1.push([k, 'extra', o, g.s[o]]);
  }
  R.units1 = Object.keys(A.units).length; R.checked1 = n1; R.bad1 = bad1.slice(0, 30); R.nbad1 = bad1.length;
  R.masked = Object.values(A.units).filter(u => u.n.includes('*')).length;
  // ── 2차 ──
  await page.goto(require('url').pathToFileURL(PAGE).href + '#manage'); await sleep(400);
  t0 = Date.now();
  await page.setInputFiles('#impFile', [f(E.files['2a']), f(E.files['2b'])]);
  await page.waitForSelector('input[name="impMode"]', {timeout: 120000}); R.t_read2 = Date.now() - t0; await sleep(300);
  R.mode2 = await page.$eval('input[name="impMode"]:checked', e => e.value);
  R.diffbox = (await txt('.diffbox')).slice(0, 700);
  const rows = await page.evaluate(() => { const {S, getDiff, diffItems} = window.__T(), imp = S.mg.imp, df = getDiff(imp); return {items: diffItems(df, imp), added: df.added.map(u => u.d + '-' + u.h), missing: df.missing.map(u => u.d + '-' + u.h), newCh: df.newCh.map(x => x.o.name + ':' + x.c.name), newOpts: df.newOpts.map(o => o.name)}; });
  const norm = x => String(x == null ? '' : x).toUpperCase();
  const key = r => [r[0], r[1], norm(r[2]), norm(r[3])].join('|');
  const exp = new Set(E.v2.items.map(r => key(r[1] === '색상 표시' ? [r[0], r[1], '', ''] : r)));
  const got = new Set(rows.items.map(r => key(r[1] === '색상 표시' ? [r[0], r[1], '', ''] : r)));
  R.diff = {got: rows.items.length, exp: E.v2.items.length, missing: [...exp].filter(x => !got.has(x)).slice(0, 25), extra: [...got].filter(x => !exp.has(x)).slice(0, 25), added: rows.added, addedExp: E.v2.adds.map(a => a[0]), missingUnits: rows.missing, missingExp: E.v2.removed, newCh: rows.newCh, newOpts: rows.newOpts};
  R.flagItems = rows.items.filter(r => r[1] === '색상 표시').slice(0, 3);
  await page.click('[data-act="diff-apply"]'); await sleep(1500);
  R.toast = await txt('#toast').catch(() => '');
  const B2 = await dump(); const bad2 = [];
  for (const [k, e] of Object.entries(E.dump2)) {
    const g = B2.units[k]; if (!g) { bad2.push([k, 'missing']); continue; }
    if (g.c !== e.c) bad2.push([k, 'c', g.c, e.c]);
    for (const [o, v] of Object.entries(e.s)) if ((g.s[o] ?? null) !== v) bad2.push([k, o, g.s[o], v]);
  }
  R.units2 = Object.keys(B2.units).length; R.nbad2 = bad2.length; R.bad2 = bad2.slice(0, 20); R.opts2 = B2.opts.map(o => o[0] + ':' + o[1].length);
  R.errors = errs;
  fs.writeFileSync(D + 'verify.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R, null, 1).slice(0, 9000));
  await b.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });
